from builtins import print

import maya.cmds as cmds

'''  
    Script:     CreateUI
    Version:    v04a
    Author:     Jeremy Baranda
    Website:    baranda3d.com

    Descr:      creates UI base from a class call
                each button either modifies a variable or
                calls a modular rigging function

'''

class Modular_AutoRigger(object):
        
    # Initialize self
    def __init__(self):
        # Window needs a name   
        self.window = "Modular_AutoRigger"
        self.title = "Modular Autorigging Toolkit"
        self.size = (400, 400)
            
        # On initialization, checks if the window exists already
        if cmds.window(self.window, exists = True):
            # If old window exists already, delete the old one
            cmds.deleteUI(self.window, window=True)
            
        # Create the new window
        self.window = cmds.window(
                            self.window,
                            title=self.title,
                            widthHeight=self.size
                        )

        cmds.columnLayout(adjustableColumn = True)

        # Create Title
        cmds.text(self.title)
        cmds.separator(height = 20)

        cmds.text(
            'Hit "Enter" after editing values to apply changes',
            font = 'plainLabelFont',
            height = 20
        )
        #
        # Initialize general auto-rig variables
        #
        self.temp_selectedJoints = []
        self.objects = []
        self.attributes = []
        self.global_selection = []
        self.global_temp_selection = []

        #                           #
        # INITIALIZE JOINTS SECTION #
        #                           #
        
        self.jointLocatorData = {}
        self.jointGroupsCreated = []
        self.created_joints_dict = {}
        
        self.jointLocators = cmds.button(
                                label = 'Create Joint Locators',
                                command = self.createJointLocators,
                            )

        self.jointRadius = 1.0
        
        self.newJointRadius = cmds.floatFieldGrp(
                                        label = 'Joint Radius',
                                        value1 = 1.0,
                                        columnAlign = [2,'center'],
                                        columnWidth = (2, 50),
                                        adjustableColumn = True,
                                        changeCommand = self.setJointRadius  
                                    )

        self.jointOrient = 'z'
        self.otherJointOrient = 'y'

        cmds.text(
                    'Primary Axis is Always X. Choose Y or Z for secondary axis',
                    font = 'plainLabelFont',
                    height = 20
                )

        self.newJointOrient = cmds.optionMenu(
                                        label = 'Secondary Axis',
                                        changeCommand = self.changeJointOrient
                                    )

        cmds.menuItem(label = 'Z')
        cmds.menuItem(label = 'Y')

        self.newJoints = cmds.button(
                            label = 'Create Joints',
                            command = self.createJoints
                        )

        self.toggleLRA = cmds.button(
                            label = 'Toggle Local Rotation Axis',
                            command = self.toggleLocalRotationAxis
                        )

        self.resetLRA = cmds.button(
                            label = 'Reset Local Rotation Axis',
                            command = self.resetLocalRotationAxis
                        )

        """
        self.createJointChain = cmds.textFieldButtonGrp(
                                    label='Joint Orientation (xyz, xzy, etc)',
                                    text = '',
                                    columnAlign = [1,'left'],
                                    changeCommand = self.testRotationOrder,
                                    buttonLabel = 'Create FK Controls',
                                    buttonCommand= self.defaultButtonPush
                                )
        """

        #
        # Create Controls Section
        #

        self.rotationOrder = 'Inherit'
        self.SDKGroupAmount = 0
        self.controlRadius = 1.0

        self.newRotationOrder = cmds.textFieldGrp(
                                    label='Controls Rotation Order (XYZ, ZXY, etc)',
                                    text = 'Inherit',
                                    columnAlign = [2,'center'],
                                    columnWidth = (2, 50),
                                    adjustableColumn = True,
                                    changeCommand = self.changeRotationOrder,
                                )

        self.newSDKGroupAmount = cmds.intFieldGrp(
                                    label= 'Set Driven Key Groups',
                                    columnAlign = [2,'center'],
                                    columnWidth = (2, 50),
                                    adjustableColumn = True,
                                    changeCommand = self.setSDKGroups
                                )

        self.newControlRadius = cmds.floatFieldGrp(
                                    label = 'Control Curve Radius',
                                    value1 = 1.0,
                                    columnAlign = [2,'center'],
                                    columnWidth = (2, 50),
                                    adjustableColumn = True,
                                    changeCommand = self.setControlRadius
                                            
                                )

        # Create FK Controls Section
        self.controls_selection = []
        
        self.FKControls = cmds.button(
                            label = 'Create FK Controls',
                            command = self.createFKControls
                        )   
        self.deleteCreated = cmds.button(
                                label = 'Delete FK Controls',
                                command = self.deleteControls
                            )
        


        
        # Show our new window
        cmds.showWindow()

    def defaultButtonPush(self, *args):
        print ('Button 1 was pushed.')



    def setSDKGroups(self, *args):
        newSDKamt = cmds.intFieldGrp(
                        self.newSDKGroupAmount,
                        query = True,
                        value1 = True
                    )
        if newSDKamt < 0:
            cmds.warning("SDK Group amount must be greater than or equal to zero.")
            return []
        print(f"SDK Grp Amt: '{newSDKamt}'")
        self.SDKGroupAmount = newSDKamt

    def changeRotationOrder(self, *args):
        '''
            Apply rotation order any selected objects.
    
            item_id is:
                1 = Inherit
                2 = XYZ
                3 = YZX
                4 = ZXY
                5 = XZY
                6 = YXZ
                7 = ZYX
        '''
        
        rotation_orders = [
            "xyz",
            "yzx",
            "zxy",
            "xzy",
            "yxz",
            "zyx"
        ]

        self.rotationOrder =  (
                            cmds.textFieldGrp(
                                self.newRotationOrder,
                                query = True,
                                text = True
                            )
                        ).strip().lower()
        print('New Rotation Order: ' + self.rotationOrder)

        # Warning data to see if rotation order is valid
        warning = True

        # Loop through list of possible rotation orders 
        for rotOrder in rotation_orders:
            # Breaks if rot order value is reset to inherit
            if self.rotationOrder ==  'inherit':
                warning = False
                break
            
            # Check if new rotation order exists in order list
            elif self.rotationOrder == rotOrder and self.rotationOrder != 'inherit':
                warning = False
                break

        # Sends warning and sets rotation order to default value
        if warning:
            cmds.warning('New rotation order not valid. Rotation orders will be set to inherit.')
            self.rotationOrder = 'inherit'

        # Gets currently selected object
        child = self.global_selection
        
        # Gets parent of child object (last selected object) and matches rotation orders
        if self.rotationOrder == 'inherit':
            parent = self.global_temp_selection
            jointRotOrder_index = cmds.getAttr(parent+'.rotateOrder')
            self.rotationOrder = rotation_orders[jointRotOrder_index]
            print(f'Rotation order set to{self.rotationOrder}')

        # Double cbecks if object exists
        if cmds.objExists(child):
            # Sets rotation order of child object to new rotation order
            cmds.xform(
                child,
                rotateOrder = self.rotationOrder,
                preserve = True
            )

    def connectAttribute(self, *args):
        '''
            intended for use when connecting lots of attributes.
            instead of calling connectAttr() function, call this function
            first need to create a list of all the objects and connections
            that need to be connected.
            optionally recursively to save code space

            useful for creating the FKIK switch, handposer, or any
            function that requires lots of attribute connections
        '''

        objects = self.objects
        attributes = self.attributes

        if len(objects) != len(attributes):
            cmds.warning("Your lists of objects and their attributes are not the same length ")
            return []
        
        for x in range(len(objects)-1):
            y = x + 1
            cmds.connectAttr(
                    f'{objects[x]}.f{attributes[x]}',
                    f'{objects[y]}.f{attributes[y]}',
            )

        self.objects = []
        self.attributes = []

    def setControlRadius(self, *args):
        radius = cmds.floatFieldGrp(
                        self.newControlRadius,
                        query = True,
                        value1 = True
                    )
        if radius <= 0:
            cmds.warning("Radius must be greater than zero.")
            return []
        self.controlRadius = radius

    def setJointRadius(self, *args):
            
            # Query the float field button in __init__ for what radius to set
            radius = cmds.floatFieldGrp(
                            self.newJointRadius,
                            query = True,
                            value1 = True
                        )
            
            # Make sure radius is not 0 and is positive
            if radius <= 0:
                cmds.warning("Radius must be greater than zero.")
                return []

            # Sets joint radius
            self.jointRadius = radius


    def createJointData(self, *args):
        '''
            create position lists & tuples for where joints are going to be located.
            adds created joint data to self.jointLocatorData
            returns nothing

            future:
            some sort of customization between:
                number of joints option
                    dynamically createsa chain (min 2 jts) that can have more added in between
                        --> can add twist joints or joints to an existing chain
                name of joints
        '''

        #
        # Default positions and names of spine
        #

        # 5 Chain
        self.jointLocatorData['spine_positions'] = [
            (0, 100, 0),  # spine base (hip height)
            (0, 110, -1),  # spine_01
            (0, 120, -1.5),  # spine_02
            (0, 130, -1),  # spine_03
        ]
        
        self.jointLocatorData['spine_names'] = [
            'spine_01_base',
            'spine_02',
            'spine_03',
            'spine_04',
        ]
        self.jointGroupsCreated.append('spine')

        # Default positions and names of neck
        self.jointLocatorData['neck_positions'] = [
            (0, 140, 0),
            (0, 148, 1),
            (0, 156, 0),
            (0, 160, 0)
        ]
        self.jointLocatorData['neck_names'] = [
            'C_neck_01_base', 
            'C_neck_02',
            'C_head_01',
            'C_head_02'
        ]
        self.jointGroupsCreated.append('neck')

        # Default positions and names of left arm
        # T-Pose
        self.jointLocatorData['arm_positions'] = [
            (15, 135, 0),  # shoulder
            (40, 135, -5),  # elbow
            (65, 135, 0),  # wrist
        ]
        self.jointLocatorData['arm_names'] = [
            'arm_shoulder_Left',
            'arm_elbow_Left',
            'arm_wrist_Left',
        ]
        self.jointGroupsCreated.append('arm')


    def createJointLocators(self, *args):
        '''
            Calling this function creates locators
            in the scene where each joint will be
        '''
        # Create joint data if it doesn't exist already
        if not self.jointLocatorData:
            self.createJointData()
            print(self.jointLocatorData)

        index = 0

        cmds.group(
            empty=True,
            name = 'joint_locators_GRP'
        )
        
        # Iterate through locator data create locators for each set of two (position and name)
        for key, positions in self.jointLocatorData.items():
            # Only iterate this loop if the current key is a position
            if not key.endswith('_positions'):
                continue

            # Get key for list of locator names for current loop
            names_key = key.replace('_positions','_names')
            names = self.jointLocatorData.get(names_key)

            # Creates warning and continues to loop if no names exist
            if names == None:
                cmds.warning("Missing matching name data:"f"{names_key}")
                continue

            # Checks if dictionary has valid (matching) position and name data
            if len(positions) != len(names):
                cmds.warning("Number of positions does not match number of names")
                continue

            
            
            # Creates locator for each name and position
            for name, position in zip(names, positions):
                # Creates locator
                locator = cmds.spaceLocator(name=f'{name}')[0]
                # Moves locator to data position
                cmds.xform(locator, worldSpace=True, translation=position)
                # Parents new locator to joint locator group
                cmds.parent(locator,'joint_locators_GRP')

                cmds.setAttr(locator + '.overrideEnabled', 1)
                cmds.setAttr(locator + '.overrideColor', 18)

    def getFirstOrLastString(self, str, first=True, *args):
        '''
            Receives a string and isolates first or last word
            Cuts til nearest underscore _
            Sends back the cutoff string
        '''
        splitString = str.split('_')

        # By default, returns first string
        if first:
            return splitString[0]

        # If specified, returns last string
        length = len(splitString)
        return splitString[length-1]

    def changeJointOrient(self, *args):
        newJointOrient =  (
                            cmds.optionMenu(
                                self.newJointOrient,
                                query = True,
                                value = True
                            )
                        ).lower()
        if newJointOrient not in ['y', 'z']:
            cmds.warning('New joint orientation not valid. Joint orientation will be set to z.')
            newJointOrient = 'z'
        self.jointOrient = newJointOrient
        print('New Joint Orientation: ' + self.jointOrient)
        

    def createJoints(self, *args):

        # Create joint data if it doesn't exist already
        if not self.jointLocatorData:
            self.createJointData()

        # Determine joint orientation
        if self.jointOrient == 'y':
            orient_order = 'xzy'
            secondary_axis = 'yup'

        elif self.jointOrient == 'z':
            orient_order = 'xyz'
            secondary_axis = 'zup'

        else:
            cmds.warning("Invalid joint orientation.")


        # Start collecting joint data to parent later
        # Initialize dictionary
        jointGroups = self.jointGroupsCreated
        createdJointDict = {}

        # Add joint groups to joint dictionary
        for group in jointGroups:
            createdJointDict[group] = []

        # Initiate list of joints to add to joint groups
        all_created_joints = []
        
        for key, positions in self.jointLocatorData.items():
    
            # Only process position entries
            if not key.endswith('_positions'):
                continue
    
            # Retrieve corresponding joint names
            # Remove '_positions' from name to find names key in dictionary
            module = key.replace('_positions', '')
            names = self.jointLocatorData.get(f'{module}_names')
    
            # Validate data
            if names is None or len(names) != len(positions):
                cmds.warning(f"Invalid joint data for {module}.")
                continue
    
            if len(names) < 2:
                cmds.warning(f"{module} requires at least two joints.")
                continue
    
            # Create individual joint chain
            module_joints = []
            

            # Create joints based on names and positions
            for name, position in zip(names, positions):
    
                cmds.select(clear=True)
    
                joint = cmds.joint(
                    name=name,
                    position=position,
                    radius=self.jointRadius
                )

                module_joints.append(joint)

            # Establish hierarchy
            for i in range(1, len(module_joints)):

                parent_result = cmds.parent(
                    module_joints[i],
                    module_joints[i-1]
                )

                # Update the child's path after parenting
                module_joints[i] = parent_result[0]
    
            # Orient the joint chain
            cmds.joint(
                module_joints[0],
                edit=True,
                orientJoint=orient_order,
                secondaryAxisOrient=secondary_axis,
                zeroScaleOrient=True,
                children=True
            )

            # Store the completed joint chain under its module name
            createdJointDict[module] = module_joints

            # Add to list of all craeted joints
            all_created_joints.extend(module_joints)

        # Store results
        self.created_joints = all_created_joints

        spine_grp = createdJointDict.get('spine')
        neck_grp = createdJointDict.get('neck')
        arm_grp = createdJointDict.get('arm')

        # Connect arm to spine
        if spine_grp and arm_grp:
            result = cmds.parent(arm_grp[0], spine_grp[-1])
            arm_grp[0] = result[0]

        # Connect neck to spine
        if spine_grp and neck_grp:
            result = cmds.parent(neck_grp[0], spine_grp[-1])
            neck_grp[0] = result[0]
    
        # Get all joints belonging to the newly created skeleton
        all_created_joints = [spine_grp[0]]

        descendants = cmds.listRelatives(
            spine_grp[0],
            allDescendents=True,
            type='joint',
            fullPath=True
        ) or []

        all_created_joints.extend(descendants)

        self.created_joints_dict = createdJointDict
        
        # Select newly created joints
        cmds.select(*all_created_joints, replace=True)

    def toggleLocalRotationAxis(self, reset=False, *args):
        '''
            one selected = hierarchy selected
            nothing selected = toggle all joints
            need reset option to set all joints to 0
        '''
        print("toggle LRA was called")
        # Get selected joints
        selection  = cmds.ls(selection=True)
        # Store current selection in global variable for later use
        # self.global_temp_selection = selection
        # If reset is True, set displayLocalAxis to 0 for all joints
        if reset:
            # Gets all joints in the scene
            selection = cmds.ls(type='joint')
            # Sets all LRA's to 0
            for joint in selection:
                cmds.setAttr(joint + '.displayLocalAxis', 0)
            return []
        # If nothing selected, toggle LRA for all joints in the scene
        elif len(selection) == 0:
            # Get all joints in the scene
            selection = cmds.ls(type='joint')
            print("No joints selected")  
        # If only one joint selected, toggle LRA for that joint and its hierarchy
        elif len(selection) == 1:
            print("selection is 1")
            # Get the hierarchy of the selected joint
            selection = cmds.listRelatives(
                            selection,
                            allDescendents = True,
                        )
        # If multiple joints selected, keep selection as is

        print (selection)
        # Toggle LRA for given selection
        for joint in selection:
            current_LRA = cmds.getAttr(joint + '.displayLocalAxis')
            if current_LRA == 1:
                new_LRA = 0 
            else: new_LRA = 1
            print(new_LRA)
            cmds.setAttr(joint + '.displayLocalAxis', new_LRA)
        '''
        # Leave original selection as current selection
        cmds.select(self.global_temp_selection, replace=True)
        # Reset global temp to empty list
        self.global_temp_selection = []
        '''
                
    def resetLocalRotationAxis(self, *args):
        '''
            Calls toggleLocalRotationAxis with reset=True
        '''
        self.toggleLocalRotationAxis(reset=True)
        
    def createFKControls(self, *args):

        # Get selected joints
        selected = cmds.ls(selection=True, type='joint', long=True)

        if not selected:
            cmds.warning("Select at least one joint.")
            return []

        # Make sure selected joints are in root-to-tip order
        for i in range(1, len(selected)):
            parent = cmds.listRelatives(
                selected[i],
                parent=True,
                type='joint',
                fullPath=True
            )

            if not parent or parent[0] != selected[i-1]:
                cmds.warning(
                    "Select a connected joint chain in root-to-tip order."
                )
                return []

        self.temp_selectedJoints = selected

        created_ctrls = []
        created_offset_groups = []

        last_ctrl = None

        # Rotation order lookup
        rotation_orders = {
            'xyz': 0,
            'yzx': 1,
            'zxy': 2,
            'xzy': 3,
            'yxz': 4,
            'zyx': 5
        }

        # Create controls for each joint
        for obj in selected:

            # Create empty offset group
            offset_grp = cmds.group(
                empty=True,
                name=obj.split('|')[-1] + '_offset_GRP'
            )

            # Match offset group to joint world position and rotation
            cmds.matchTransform(
                offset_grp,
                obj,
                position=True,
                rotation=True
            )

            # Parent offset group under previous control
            if last_ctrl:
                cmds.parent(offset_grp, last_ctrl)

            parent_grp = offset_grp

            # Create SDK groups
            for i in range(self.SDKGroupAmount):

                sdk_grp = cmds.group(
                    empty=True,
                    name=obj.split('|')[-1] + f'_SDK{i+1:02d}_GRP'
                )

                cmds.parent(sdk_grp, parent_grp)

                # Reset local transforms
                cmds.setAttr(sdk_grp + '.translate', 0, 0, 0)
                cmds.setAttr(sdk_grp + '.rotate', 0, 0, 0)
                cmds.setAttr(sdk_grp + '.scale', 1, 1, 1)

                parent_grp = sdk_grp

            # Create control curve
            ctrl_curve = cmds.circle(
                center=(0, 0, 0),
                normal=(1, 0, 0),
                radius=self.controlRadius,
                degree=3,
                sections=8,
                constructionHistory=False,
                name=obj.split('|')[-1] + '_CTRL'
            )[0]

            # Parent control under the final group
            cmds.parent(ctrl_curve, parent_grp)

            # Zero local control transforms
            cmds.setAttr(ctrl_curve + '.translate', 0, 0, 0)
            cmds.setAttr(ctrl_curve + '.rotate', 0, 0, 0)
            cmds.setAttr(ctrl_curve + '.scale', 1, 1, 1)

            # Apply rotation order
            if self.rotationOrder == 'inherit':
                order = cmds.getAttr(obj + '.rotateOrder')
            else:
                order = rotation_orders.get(self.rotationOrder, 0)

            cmds.setAttr(ctrl_curve + '.rotateOrder', order)

            # Set control color
            shape = cmds.listRelatives(
                ctrl_curve,
                shapes=True
            )[0]

            cmds.setAttr(shape + '.overrideEnabled', 1)
            cmds.setAttr(shape + '.overrideColor', 18)

            # Connect control rotation to joint rotation
            cmds.orientConstraint(
                ctrl_curve,
                obj,
                maintainOffset=False
            )

            # Track created objects
            created_ctrls.append(ctrl_curve)
            created_offset_groups.append(offset_grp)

            last_ctrl = ctrl_curve

        # Store created controls and groups
        self.global_selection = created_offset_groups

        # Select controls
        cmds.select(created_ctrls, replace=True)

        return created_ctrls

    def deleteControls(self, *args):

        if not self.controls_selection:
            cmds.warning("No FK controls to delete.")
            return

        cmds.delete(self.controls_selection)

        self.controls_selection = []

        if self.temp_selectedJoints:
            cmds.select(self.temp_selectedJoints, replace=True)

        self.temp_selectedJoints = []

myWindow = Modular_AutoRigger()


